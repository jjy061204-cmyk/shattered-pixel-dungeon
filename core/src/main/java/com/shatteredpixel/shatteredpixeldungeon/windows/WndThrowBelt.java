/*
 * Shattered Pixel Dungeon 모드: 사냥꾼 투척수의 투척 슬롯 창 (12-25)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ThrowerBelt;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.Button;
import com.shatteredpixel.shatteredpixeldungeon.ui.IconButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.Icons;
import com.shatteredpixel.shatteredpixeldungeon.ui.QuickSlotButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;

//슬롯 세 줄: 누르면 바로 던질 곳을 고름, 빈 줄은 등록할 아이템을 고름, 오른쪽 X는 등록 해제
public class WndThrowBelt extends Window {

	private static final int WIDTH = 124, ROW = 24, GAP = 2;

	private final ThrowerBelt belt;
	private final int width;

	public WndThrowBelt( ThrowerBelt belt ){
		super();
		this.belt = belt;
		Hero hero = Dungeon.hero;
		width = (int) Math.min( WIDTH, PixelScene.uiCamera.width - chrome.marginHor() );

		RenderedTextBlock title = PixelScene.renderTextBlock( Messages.titleCase( Messages.get( this, "title" ) ), 9 );
		title.hardlight( TITLE_COLOR );
		title.setPos( (width - title.width()) / 2f, 1 );
		PixelScene.align( title );
		add( title );

		float y = title.bottom() + GAP + 1;
		for (int i = 0; i < ThrowerBelt.SLOTS; i++){
			Row r = new Row( i );
			add( r );
			r.setRect( 0, y, width, ROW );
			y += ROW + GAP;
		}

		SpiritBow bow = ThrowerBelt.bow();
		float sb = bow.strBonus( hero );
		float lo = bow.augment.damageFactor( bow.min() ) + sb, hi = bow.augment.damageFactor( bow.max() ) + sb;
		float ex = ThrowerBelt.extraMult( hero );
		RenderedTextBlock info = PixelScene.renderTextBlock( Messages.get( this, "info",
				Math.round( lo * ThrowerBelt.MULT ), Math.round( hi * ThrowerBelt.MULT ),
				Math.max( 1, Math.round( lo * ex ) ), Math.max( 1, Math.round( hi * ex ) ) ), 6 );
		info.maxWidth( width );
		info.setPos( 0, y + 1 );
		PixelScene.align( info );
		add( info );
		resize( width, (int) Math.ceil( info.bottom() ) + 1 );
	}

	private void pick(){
		GameScene.selectItem( new WndBag.ItemSelector() {
			@Override
			public String textPrompt() {
				return Messages.get( WndThrowBelt.class, "pick" );
			}
			@Override
			public boolean itemSelectable( Item item ) {
				return ThrowerBelt.eligible( item ) && !ThrowerBelt.registered( item );
			}
			@Override
			public void onSelect( Item item ) {
				if (item != null) belt.register( item );
				GameScene.show( new WndThrowBelt( belt ) );
			}
		} );
	}

	private class Row extends Button {

		private final int slot;
		private final Item item, shown;
		private final ColorBlock bg, cell;
		private final Image icon;
		private final RenderedTextBlock name, state;
		private IconButton off;

		Row( int slot ){
			super();
			this.slot = slot;
			item = belt.item( slot );
			shown = belt.shown( slot );
			boolean empty = belt.empty( slot );

			bg = new ColorBlock( 1, 1, empty ? 0x22000000 : 0x44000000 );
			addToBack( bg );
			cell = new ColorBlock( 20, 20, empty ? 0x9953564D : 0x99506A44 );
			add( cell );
			if (shown != null){
				icon = new ItemSprite( shown );
				if (item == null) icon.alpha( 0.45f );
			} else {
				icon = Icons.get( Icons.PLUS );
				icon.alpha( 0.7f );
			}
			add( icon );

			name = PixelScene.renderTextBlock( shown != null ? Messages.titleCase( item != null ? item.title() : shown.name() ) : Messages.get( WndThrowBelt.class, "empty" ), 7 );
			name.hardlight( empty ? 0xAAAAAA : item != null ? 0xFFFFFF : 0x999999 );
			add( name );
			String st = empty ? "tap_empty" : item == null ? "away" : item.isEquipped( Dungeon.hero ) ? "worn" : "ready";
			state = PixelScene.renderTextBlock( Messages.get( WndThrowBelt.class, st ), 6 );
			state.hardlight( empty || item == null ? 0x888888 : 0xA8D890 );
			add( state );

			if (!empty){
				off = new IconButton( Icons.get( Icons.CLOSE ) ){
					@Override
					protected void onClick() {
						belt.unregister( Row.this.slot );
						WndThrowBelt.this.hide();
						GameScene.show( new WndThrowBelt( belt ) );
					}
					@Override
					protected String hoverText() {
						return Messages.get( WndThrowBelt.class, "off" );
					}
				};
				add( off );
			}
		}

		@Override
		protected void layout() {
			super.layout();
			bg.x = x; bg.y = y;
			bg.size( width, height );
			cell.x = x + 2; cell.y = y + 2;
			icon.x = cell.x + (20 - icon.width()) / 2f;
			icon.y = cell.y + (20 - icon.height()) / 2f;
			PixelScene.align( icon );
			float right = off != null ? 20 : 2;
			name.maxWidth( (int) (width - 26 - right) );
			state.maxWidth( (int) (width - 26 - right) );
			float h = name.height() + 2 + state.height();
			name.setPos( x + 26, y + (height - h) / 2f );
			PixelScene.align( name );
			state.setPos( x + 26, name.bottom() + 2 );
			PixelScene.align( state );
			if (off != null){
				off.setRect( x + width - 20, y + 2, 20, 20 );
				hotArea.width = width - 20;
			}
		}

		@Override
		protected void onPointerDown() {
			bg.brightness( 1.6f );
			Sample.INSTANCE.play( Assets.Sounds.CLICK );
		}

		@Override
		protected void onPointerUp() {
			bg.resetColor();
		}

		@Override
		protected void onClick() {
			Hero hero = Dungeon.hero;
			if (hero == null || !hero.isAlive() || !hero.ready) return;
			if (belt.empty( slot )){
				WndThrowBelt.this.hide();
				pick();
			} else if (item != null){
				WndThrowBelt.this.hide();
				item.execute( hero, Item.AC_THROW );
				int q = Dungeon.quickslot.getSlot( item );
				if (q >= 0) QuickSlotButton.useTargeting( q );
			}
		}

		//길게 누르면 아이템 정보
		@Override
		protected boolean onLongClick() {
			if (shown == null) return false;
			GameScene.show( new WndInfoItem( item != null ? item : shown ) );
			return true;
		}
	}
}
