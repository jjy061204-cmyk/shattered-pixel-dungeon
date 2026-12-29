/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마법이나 검술 기술을 퀵슬롯(마법은 화면의 행동 버튼에도)에 등록하는 창 (12-29 밤, 사용자 요청). 마법 창·검술 창에서 길게 누르면 열림
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.QuickSlot;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.SkillSlot;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.Button;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.audio.Sample;

public class WndSkillSlots extends Window {

	private static final int WIDTH = 120, GAP = 3, CELL = 19;

	private final SkillSlot skill;

	public WndSkillSlots( final SkillSlot skill ){
		super();
		this.skill = skill;

		IconTitle title = new IconTitle( skill.icon(), Messages.titleCase( skill.name() ) );
		title.setRect( 0, 0, WIDTH, 0 );
		add( title );

		RenderedTextBlock msg = PixelScene.renderTextBlock( Messages.get( this, "message" ), 6 );
		msg.maxWidth( WIDTH );
		msg.setPos( 0, title.bottom() + GAP );
		add( msg );

		float y = msg.bottom() + GAP + 1, step = (WIDTH - CELL) / (float) (QuickSlot.SIZE - 1);
		for (int i = 0; i < QuickSlot.SIZE; i++){
			Cell c = new Cell( i );
			c.setRect( (int) (i * step), y, CELL, CELL + 1 );
			add( c );
		}
		y += CELL + 1 + GAP + 1;

		//마법은 화면 오른쪽의 행동 버튼에도 (예전의 빠른 시전)
		final Mana mana = skill.spell() == null ? null : Mana.of( Dungeon.hero );
		if (mana != null){
			final boolean on = mana.quick() == skill.spell();
			RedButton b = new RedButton( Messages.get( this, on ? "action_off" : "action_on" ), 7 ){
				@Override
				protected void onClick(){
					hide();
					mana.setQuick( skill.spell() );
				}
			};
			b.setRect( 0, y, WIDTH, 16 );
			add( b );
			y = b.bottom();
		} else y -= GAP;
		resize( WIDTH, (int) Math.ceil( y ) );
	}

	private class Cell extends Button {
		private final int slot;
		private final ColorBlock edge, body;
		private ItemSprite icon = null;
		private final BitmapText num;
		private final boolean here;

		Cell( int slot ){
			this.slot = slot;
			Item it = Dungeon.quickslot.getItem( slot );
			here = it instanceof SkillSlot && ((SkillSlot) it).same( skill );
			edge = new ColorBlock( 1, 1, here ? 0xFFE0B040 : 0xFF7A8090 );
			body = new ColorBlock( 1, 1, here ? 0xFF5A4420 : 0xFF2A2E38 );
			num = new BitmapText( Integer.toString( slot + 1 ), PixelScene.pixelFont );
			num.measure();
			num.hardlight( here ? 0xFFE9A8 : 0xAAB0C0 );
			add( edge );
			add( body );
			if (it != null){
				icon = new ItemSprite( it );
				if (it.quantity() == 0) icon.alpha( 0.35f );
				add( icon );
			}
			add( num );
		}

		@Override
		protected void layout(){
			super.layout();
			if (num == null) return;
			edge.size( width, height );         edge.x = x;     edge.y = y;
			body.size( width - 2, height - 2 ); body.x = x + 1; body.y = y + 1;
			if (icon != null){
				icon.x = x + (width - icon.width()) / 2f;
				icon.y = y + (height - icon.height()) / 2f;
				PixelScene.align( icon );
			}
			num.x = x + 2;
			num.y = y + 1;
			PixelScene.align( num );
		}

		@Override
		protected void onPointerDown(){
			body.brightness( 1.4f );
			Sample.INSTANCE.play( Assets.Sounds.CLICK );
		}

		@Override
		protected void onPointerUp(){ body.resetColor(); }

		@Override
		protected void onClick(){
			hide();
			if (here) SkillSlot.clear( slot );
			else SkillSlot.put( slot, skill );
		}

		@Override
		protected String hoverText(){ return Messages.titleCase( Messages.get( WndKeyBindings.class, "quickslot_" + (slot + 1) ) ); }
	}
}
