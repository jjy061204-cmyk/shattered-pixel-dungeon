/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 막대 장인의 세공 창 (12-28): 위에 완성될 막대, 그 아래 부품 자리 셋(겹장식 특성이 있으면 넷), 고른 자리에 끼울 수 있는 부품들, 부품 설명, 조립·분해
 *  세로 화면은 한 줄로, 가로 화면은 두 칸으로 나눠 놓음
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandPart;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Group;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.ui.Component;

import java.util.ArrayList;

public class WndWandKit extends Window {

	private static final int WIDTH = 124, WIDTH_L = 248, GAP = 2, CELL = 18, ON = 0xCC6A6030, OFF = 0x66303030;

	//자리: 자루·장식·둘째 장식·마법 (WandKit.parts의 차례)
	private static final int[] KIND = { WandKit.BASE, WandKit.ORN, WandKit.ORN, WandKit.MAGIC };

	private final WandKit kit;
	private final int width;
	private final boolean wide;
	private Item target = null;                       //세공 중인 막대나 지팡이 (null이면 새로 조립)
	private WandPart[] own = new WandPart[4], pick = new WandPart[4];
	private int slot = 0;
	private Group body;

	public WndWandKit( WandKit kit ){
		super();
		this.kit = kit;
		wide = PixelScene.landscape();
		width = (int) Math.min( wide ? WIDTH_L : WIDTH, PixelScene.uiCamera.width - chrome.marginHor() );
		use( null );
	}

	private static boolean layered(){
		return Dungeon.hero.pointsInTalent( Talent.LAYERED_ORNAMENT ) > 0;
	}

	private void use( Item item ){
		target = item;
		own = item == null ? new WandPart[4] : WandKit.parts( WandKit.wandOf( item ) );
		pick = own.clone();
		if (item == null){
			//새로 조립: 가진 것 가운데 첫 자루와 첫 마법을 골라 둠
			for (WandPart p : WandPart.values()){
				if (pick[0] == null && kit.count( WandKit.BASE, p ) > 0) pick[0] = p;
				if (pick[3] == null && kit.count( WandKit.MAGIC, p ) > 0) pick[3] = p;
			}
			slot = 0;
		}
		build();
	}

	//이 자리에 끼울 수 있는 개수: 담긴 것 + 지금 막대의 것 - 다른 장식 자리에 고른 것
	private int free( int s, WandPart p ){
		int n = kit.count( KIND[s], p );
		if (s == 0 || s == 3) return n + (own[s] == p ? 1 : 0);
		int other = s == 1 ? 2 : 1;
		if (own[1] == p) n++;
		if (own[2] == p) n++;
		return n - (pick[other] == p ? 1 : 0);
	}

	private boolean changed(){
		if (pick[0] == null || pick[3] == null) return false;
		if (target == null) return true;
		for (int i = 0; i < 4; i++) if (pick[i] != own[i]) return true;
		return false;
	}

	private void build(){
		if (body != null){
			remove( body );
			body.destroy();
		}
		body = new Group();
		add( body );
		final Hero hero = Dungeon.hero;
		int half = wide ? (width - 6) / 2 : width;

		//완성될 막대
		boolean ready = pick[0] != null && pick[3] != null;
		Wand made = ready ? WandKit.assemble( pick[0], pick[1], pick[2], pick[3] ) : null;
		int lvl = target == null ? (pick[0] == null ? 0 : Math.max( 0, kit.bestLevel( pick[0] ) ))
				: pick[0] == own[0] ? target.trueLevel() : Math.max( target.trueLevel(), kit.bestLevel( pick[0] ) );
		ColorBlock bg = new ColorBlock( half, 34, 0x44000000 );
		body.add( bg );
		Image icon = made == null ? new ItemSprite( ItemSpriteSheet.WAND_HOLDER ) : new ItemSprite( made.image() );
		icon.origin.set( 0, 0 );
		icon.scale.set( 2 );
		icon.x = (34 - icon.width()) / 2f;
		icon.y = (34 - icon.height()) / 2f;
		PixelScene.align( icon );
		body.add( icon );
		String title = made == null ? Messages.get( this, "nothing" ) : Messages.titleCase( target instanceof MagesStaff ? made.staffName() : made.name() );
		RenderedTextBlock name = text( title + (made != null && lvl > 0 ? " +" + lvl : ""), 7, made == null ? 0xAAAAAA : TITLE_COLOR, half - 38 );
		name.setPos( 36, 3 );
		PixelScene.align( name );
		RedButton choose = new RedButton( Messages.get( this, target == null ? "choose" : "other" ), 6 ){
			@Override
			protected void onClick() {
				chooseTarget();
			}
		};
		body.add( choose );
		choose.setRect( 36, 21, half - 38, 12 );
		float y = 34 + GAP;

		//부품 자리
		int n = layered() ? 4 : 3, i = 0;
		float w = (half - (n - 1)*GAP) / (float) n;
		for (int s = 0; s < 4; s++){
			if (s == 2 && !layered()) continue;
			SlotTab t = new SlotTab( s );
			body.add( t );
			t.setRect( i++ * (w + GAP), y, w, 33 );
		}
		y += 33 + GAP;

		//끼울 수 있는 부품
		float left = wide ? half + 6 : 0, py = wide ? 0 : y;
		ArrayList<WandPart> list = new ArrayList<>();
		for (WandPart p : WandPart.values()) if (free( slot, p ) > 0) list.add( p );
		boolean none = slot == 1 || slot == 2;
		int cols = (half + 2) / (CELL + 2), count = list.size() + (none ? 1 : 0);
		if (count == 0){
			RenderedTextBlock t = text( Messages.get( this, "empty" ), 6, 0xAAAAAA, half );
			t.setPos( left, py + 2 );
			PixelScene.align( t );
			py = t.bottom() + 3;
		} else {
			float gx = left + (half - (cols*(CELL + 2) - 2)) / 2f;
			for (int k = 0; k < count; k++){
				PartCell c = new PartCell( none ? (k == 0 ? null : list.get( k - 1 )) : list.get( k ) );
				body.add( c );
				c.setRect( gx + k%cols * (CELL + 2), py + k/cols * (CELL + 2), CELL, CELL );
			}
			py += ((count - 1)/cols + 1) * (CELL + 2) + 1;
		}

		//고른 부품의 설명
		WandPart p = pick[slot];
		String head = p == null ? (none ? Messages.get( this, "plain" ) : Messages.get( this, "nothing" )) : WandKit.partName( KIND[slot], p );
		String desc = p == null ? (none ? Messages.get( this, "plain_desc" ) : "") : slot == 0 ? p.baseDesc() : slot == 3 ? p.magicDesc() : p.ornamentDesc();
		RenderedTextBlock t = text( Messages.titleCase( head ), 7, TITLE_COLOR, half );
		t.setPos( left, py + 1 );
		PixelScene.align( t );
		t = text( desc, 6, 0, half );
		t.setPos( left, py + 11 );
		PixelScene.align( t );
		py = t.bottom() + 3;

		//단추
		float by = wide ? y : py;
		RedButton craft = new RedButton( Messages.get( this, target == null ? "do_make" : "do_change" ), 7 ){
			@Override
			protected void onClick() {
				if (!hero.ready) return;
				hide();
				kit.craft( hero, target, pick[0], pick[1], pick[2], pick[3] );
			}
		};
		craft.textColor( TITLE_COLOR );
		craft.enable( changed() );
		body.add( craft );
		boolean split = target instanceof Wand;
		craft.setRect( 0, by, split ? (half - GAP)/2f : half, 17 );
		if (split){
			RedButton apart = new RedButton( Messages.get( this, "do_split" ), 7 ){
				@Override
				protected void onClick() {
					if (!hero.ready) return;
					hide();
					kit.dismantle( hero, (Wand) target );
				}
			};
			body.add( apart );
			apart.setRect( craft.right() + GAP, by, half - craft.width() - GAP, 17 );
		}
		resize( width, (int) Math.ceil( Math.max( craft.bottom(), py ) ) );
	}

	private RenderedTextBlock text( String s, int size, int color, int maxWidth ){
		RenderedTextBlock t = PixelScene.renderTextBlock( s, size );
		t.maxWidth( maxWidth );
		if (color != 0) t.hardlight( color );
		body.add( t );
		return t;
	}

	private void chooseTarget(){
		GameScene.selectItem( new WndBag.ItemSelector() {
			@Override
			public String textPrompt() {
				return Messages.get( WndWandKit.class, "prompt" );
			}
			@Override
			public boolean itemSelectable( Item item ) {
				return (item instanceof Wand || item instanceof MagesStaff) && WandKit.wandOf( item ) != null && WandKit.parts( WandKit.wandOf( item ) ) != null;
			}
			@Override
			public void onSelect( Item item ) {
				if (item == null){
					if (target != null) use( null );
					return;
				}
				String no = WandKit.cannot( item );
				if (no != null) GLog.w( no );
				else use( item );
			}
		} );
	}

	//부품 자리 하나: 이름표, 끼운 부품 그림, 부품 이름
	private class SlotTab extends Component {

		private final int s;
		private final ColorBlock bg;
		private final RenderedTextBlock label, name;
		private final Image icon;
		private final Hot hot;

		SlotTab( int s ){
			super();
			this.s = s;
			bg = new ColorBlock( 1, 1, slot == s ? ON : OFF );
			add( bg );
			label = PixelScene.renderTextBlock( Messages.get( WndWandKit.class, "slot_" + s ), 5 );
			label.hardlight( slot == s ? TITLE_COLOR : 0x999999 );
			add( label );
			icon = pick[s] == null ? new ItemSprite( ItemSpriteSheet.WAND_HOLDER ) : new ItemSprite( ItemSpriteSheet.Craft.part( KIND[s], pick[s] ) );
			if (pick[s] == null) icon.alpha( 0.3f );
			add( icon );
			String n = pick[s] == null ? Messages.get( WndWandKit.class, s == 0 || s == 3 ? "nothing" : "plain" ) : s == 3 ? pick[s].magicName() : WandKit.partName( KIND[s], pick[s] );
			name = PixelScene.renderTextBlock( n, 5 );
			add( name );
			hot = new Hot(){
				@Override
				protected void onClick() {
					Sample.INSTANCE.play( Assets.Sounds.CLICK );
					slot = SlotTab.this.s;
					build();
				}
			};
			add( hot );
		}

		@Override
		protected void layout() {
			super.layout();
			bg.x = x;
			bg.y = y;
			bg.size( width, height );
			label.setPos( x + (width - label.width()) / 2f, y + 1 );
			PixelScene.align( label );
			icon.x = x + (width - icon.width()) / 2f;
			icon.y = y + 8;
			PixelScene.align( icon );
			while (name.width() > width - 1 && name.text().length() > 2) name.text( name.text().substring( 0, name.text().length() - 1 ) );
			name.setPos( x + (width - name.width()) / 2f, y + height - name.height() - 2 );
			PixelScene.align( name );
			hot.setRect( x, y, width, height );
		}
	}

	private abstract static class Hot extends com.shatteredpixel.shatteredpixeldungeon.ui.Button {
	}

	private class PartCell extends Component {

		private final ColorBlock bg;
		private final Image icon;
		private final BitmapText count;
		private final Hot hot;

		PartCell( final WandPart p ){
			super();
			bg = new ColorBlock( 1, 1, pick[slot] == p ? ON : OFF );
			add( bg );
			icon = p == null ? new ItemSprite( ItemSpriteSheet.WAND_HOLDER ) : new ItemSprite( ItemSpriteSheet.Craft.part( KIND[slot], p ) );
			if (p == null) icon.alpha( 0.3f );
			add( icon );
			int n = p == null ? 0 : free( slot, p ), best = p == null || slot != 0 ? 0 : Math.max( kit.bestLevel( p ), target != null && own[0] == p ? target.trueLevel() : 0 );
			count = new BitmapText( best > 0 ? "+" + best : n > 1 ? Integer.toString( n ) : "", PixelScene.pixelFont );
			if (best > 0) count.hardlight( 0x44FF44 );
			count.measure();
			add( count );
			hot = new Hot(){
				@Override
				protected void onClick() {
					Sample.INSTANCE.play( Assets.Sounds.CLICK );
					pick[slot] = p;
					build();
				}
				@Override
				protected String hoverText() {
					return p == null ? null : WandKit.partName( KIND[slot], p );
				}
			};
			add( hot );
		}

		@Override
		protected void layout() {
			super.layout();
			bg.x = x;
			bg.y = y;
			bg.size( width, height );
			icon.x = x + (width - icon.width()) / 2f;
			icon.y = y + (height - icon.height()) / 2f;
			PixelScene.align( icon );
			count.x = x + width - count.width() - 1;
			count.y = y + height - count.baseLine() - 1;
			PixelScene.align( count );
			hot.setRect( x, y, width, height );
		}
	}
}
