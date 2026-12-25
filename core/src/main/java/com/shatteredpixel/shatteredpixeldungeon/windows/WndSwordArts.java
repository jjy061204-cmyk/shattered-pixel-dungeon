/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 기사단장의 검술 창 (12-25): 자세 바꾸기와 기세를 쓰는 검술 기술
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.SPDSettings;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Swordsmanship;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordStyle;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.Button;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.ui.IconButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.Icons;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.audio.Sample;


public class WndSwordArts extends Window {

	private static final int WIDTH = 122, GAP = 3;
	private static final int DARK = 0xFF14161E, PANEL = 0xFF262B38, EDGE = 0xFF4A5264, GOLD = 0xFFD8B050;

	private final Swordsmanship sword;
	private final Hero hero;

	public WndSwordArts( final Swordsmanship sword, final Hero hero ){
		super();
		this.sword = sword;
		this.hero = hero;
		final SwordStyle style = sword.style();

		IconTitle title = new IconTitle( new HeroIcon( sword.actionIcon() ), style.title() );
		title.setRect( 0, 0, WIDTH - 18, 0 );
		title.color( style.color );
		add( title );
		IconButton info = new IconButton( Icons.INFO.get() ){
			@Override
			protected void onClick(){
				GameScene.show( new WndTitledMessage( new HeroIcon( sword.actionIcon() ), style.title(), sword.desc() + "\n\n" + Messages.get( WndSwordArts.class, "help" ) ) );
			}
		};
		info.setRect( WIDTH - 16, 0, 16, 16 );
		add( info );

		float y = title.bottom() + GAP;

		//자세 둘: 지금 자세는 밝게
		float w = (WIDTH - GAP) / 2f;
		StanceButton atk = new StanceButton( false ), def = new StanceButton( true );
		atk.setRect( 0, y, w, 18 );
		def.setRect( w + GAP, y, w, 18 );
		add( atk );
		add( def );
		y += 18 + GAP;

		//기세: 칸 여섯
		RenderedTextBlock mt = PixelScene.renderTextBlock( Messages.get( this, "momentum" ), 6 );
		mt.hardlight( 0xE8DCC0 );
		mt.setPos( 0, y + 1 );
		add( mt );
		float px = mt.right() + 4;
		float pw = Math.min( 12, (WIDTH - px) / Swordsmanship.MAX_MOMENTUM - 1 );
		for (int i = 0; i < Swordsmanship.MAX_MOMENTUM; i++){
			block( px + i * (pw + 1), y + 1, pw, 6, DARK );
			if (i < sword.momentum()){
				block( px + i * (pw + 1) + 1, y + 2, pw - 2, 4, 0xFFC04030 );
				block( px + i * (pw + 1) + 1, y + 2, pw - 2, 1, 0xFFF08858 );
			}
		}
		y += Math.max( mt.height(), 8 ) + GAP;

		for (SwordArt a : SwordArt.of( style )){
			ArtButton b = new ArtButton( a );
			b.setRect( 0, y, WIDTH, 0 );
			add( b );
			y = b.bottom() + 2;
		}
		resize( WIDTH, (int) Math.ceil( y - 2 ) );
		if (SPDSettings.interfaceSize() != 2 && !PixelScene.landscape()) offset( 0, (int) (GameScene.uiCamera.height / 2 - 40 - height / 2) );
	}

	private void block( float x, float y, float w, float h, int color ){
		ColorBlock b = new ColorBlock( w, h, color );
		b.x = x;
		b.y = y;
		add( b );
	}

	private class StanceButton extends Button {
		private final boolean guard;
		private final ColorBlock edge, body;
		private final HeroIcon icon;
		private final RenderedTextBlock name;

		StanceButton( boolean guard ){
			this.guard = guard;
			boolean now = sword.guarding() == guard;
			edge = new ColorBlock( 1, 1, now ? GOLD : EDGE );
			body = new ColorBlock( 1, 1, now ? guard ? 0xFF2C4470 : 0xFF6A2A22 : DARK );
			icon = new HeroIcon( guard ? HeroIcon.STANCE_GUARD : HeroIcon.STANCE_ATTACK );
			name = PixelScene.renderTextBlock( Messages.get( WndSwordArts.class, guard ? "guard" : "attack" ), 6 );
			if (!now){
				icon.alpha( 0.55f );
				name.hardlight( 0x9098A8 );
			}
			add( edge ); add( body ); add( icon ); add( name );
		}

		@Override
		protected void layout(){
			super.layout();
			if (edge == null) return;
			edge.size( width, height ); edge.x = x; edge.y = y;
			body.size( width - 2, height - 2 ); body.x = x + 1; body.y = y + 1;
			icon.x = x + 2; icon.y = y + 1;
			PixelScene.align( icon );
			name.setPos( icon.x + 17 + (width - 20 - name.width()) / 2f, y + (height - name.height()) / 2f );
			PixelScene.align( name );
		}

		@Override
		protected void onClick(){
			hide();
			if (sword.guarding() != guard) sword.swap();
		}
	}

	private class ArtButton extends Button {
		private final SwordArt art;
		private final ColorBlock edge, body;
		private final HeroIcon icon;
		private final RenderedTextBlock name, cost, desc;

		ArtButton( SwordArt art ){
			this.art = art;
			boolean can = art.canUse( hero );
			edge = new ColorBlock( 1, 1, can ? 0xFF7A8498 : EDGE );
			body = new ColorBlock( 1, 1, can ? PANEL : DARK );
			icon = new HeroIcon( art.icon() );
			name = PixelScene.renderTextBlock( art.title(), 7 );
			cost = PixelScene.renderTextBlock( Messages.get( WndSwordArts.class, "cost", art.cost ), 6 );
			desc = PixelScene.renderTextBlock( art.desc( hero ), 5 );
			name.hardlight( can ? art.style.color : 0x8890A0 );
			cost.hardlight( can ? 0xF09868 : 0x806058 );
			desc.hardlight( can ? 0xDDE2EA : 0x8890A0 );
			if (!can) icon.alpha( 0.45f );
			add( edge ); add( body ); add( icon ); add( name ); add( cost ); add( desc );
		}

		@Override
		protected void layout(){
			if (edge == null) return;
			icon.x = x + 3;
			name.setPos( x + 22, y + 3 );
			cost.setPos( x + width - 4 - cost.width(), y + 3.5f );
			desc.maxWidth( (int) width - 26 );
			desc.setPos( x + 22, name.bottom() + 2 );
			height = Math.max( 22, desc.bottom() + 3 - y );
			icon.y = y + (height - 16) / 2f;
			edge.size( width, height ); edge.x = x; edge.y = y;
			body.size( width - 2, height - 2 ); body.x = x + 1; body.y = y + 1;
			PixelScene.align( icon ); PixelScene.align( name ); PixelScene.align( cost ); PixelScene.align( desc );
			super.layout();
		}

		@Override
		protected void onPointerDown(){
			body.brightness( 1.3f );
			Sample.INSTANCE.play( Assets.Sounds.CLICK );
		}

		@Override
		protected void onPointerUp(){ body.resetColor(); }

		@Override
		protected void onClick(){
			hide();
			art.use( hero );
		}
	}
}
