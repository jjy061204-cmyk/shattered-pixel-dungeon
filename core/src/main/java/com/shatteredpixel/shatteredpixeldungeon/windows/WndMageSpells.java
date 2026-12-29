/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마도사의 마법 창 (12-25): 성서·성배 창처럼 — 누르면 쓰고, 길게 누르면 빠른 시전 버튼에 등록, i로 설명
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.SPDSettings;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageGrand;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School;
import com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.Button;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.ui.IconButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.Icons;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.ColorBlock;
import com.watabou.utils.DeviceCompat;

import java.util.ArrayList;

public class WndMageSpells extends Window {

	private static final int BTN = 20;

	//가로 화면에서는 넓게 펴서 학파 마법 여덟을 한 줄에 (세로는 네 개씩 두 줄)
	private final boolean wide = PixelScene.landscape();
	private final int WIDTH = wide ? 208 : 120;

	private final Mana mana;

	public WndMageSpells( final ArcaneTome tome, final Hero hero, final boolean info ){
		super();
		mana = Mana.of( hero );
		chrome.hardlight( 0xB4CCF0 );

		IconTitle title = info
				? new IconTitle( Icons.INFO.get(), Messages.titleCase( Messages.get( this, "info_title" ) ) )
				: new IconTitle( book( tome ), Messages.titleCase( Messages.get( this, "use_title" ) ) );
		title.setRect( 0, 0, WIDTH, 0 );
		title.color( 0x9CD8FF );
		add( title );

		IconButton btnInfo = new IconButton( info ? book( tome ) : Icons.INFO.get() ){
			@Override
			protected void onClick(){
				GameScene.show( new WndMageSpells( tome, hero, !info ) );
				hide();
			}
		};
		btnInfo.setRect( WIDTH - 16, 0, 16, 16 );
		add( btnInfo );

		boolean bare = ArcaneTome.equipped( hero ) == null;
		RenderedTextBlock msg = PixelScene.renderTextBlock( bare ? Messages.get( this, "bare", Math.round( 100 * (1f - MageCast.BARE_MULT) ) ) : Messages.get( this, info ? "info_desc" : DeviceCompat.isDesktop() ? "use_desc_desktop" : "use_desc_mobile" ), 6 );
		msg.maxWidth( WIDTH );
		if (bare) msg.hardlight( 0xFFC070 );
		msg.setPos( 0, title.bottom() + 4 );
		add( msg );

		//마나: 파란 막대
		float gy = msg.bottom() + 4;
		block( 0, gy, WIDTH, 11, 0xFF060A18 );
		block( 1, gy + 1, WIDTH - 2, 9, 0xFF101C40 );
		int fill = Math.round( (WIDTH - 2) * Math.min( 1f, mana.current() / (float) Math.max( 1, mana.max() ) ) );
		if (fill > 0){
			block( 1, gy + 1, fill, 9, 0xFF2C62B8 );
			block( 1, gy + 1, fill, 2, 0xFF62AEEC );
			block( 1, gy + 8, fill, 2, 0xFF1C4080 );
		}
		RenderedTextBlock left = PixelScene.renderTextBlock( Messages.get( this, "mana", mana.current(), mana.max() ), 6 );
		left.hardlight( 0xE8F4FF );
		left.setPos( (WIDTH - left.width()) / 2f, gy + (11 - left.height()) / 2f + 0.5f );
		PixelScene.align( left );
		add( left );

		School school = School.of( hero );
		ArrayList<MageSpell> free = MageSpell.colorless();
		if (school == School.GRAND) free.add( MageSpell.COLLAPSE );   //대마법사의 전용 마법은 무색 마법 옆에
		float y = row( free, Messages.get( this, school == School.GRAND ? "colorless_grand" : "colorless" ), 0x9CD8FF, gy + 15, hero, info );
		if (school == School.GRAND){
			//대마법사: 학파를 골라 보는 칸 열하나 (12-29)
			school = mana.tab();
			y = tabs( tome, hero, info, y + 3 );
		}
		if (school != null){
			ArrayList<MageSpell> low = MageSpell.ofSchool( school, false ), high = MageSpell.ofSchool( school, true );
			if (wide){
				low.addAll( high );
				y = row( low, school.sub.title(), school.color, y + 5, hero, info );
			} else {
				y = row( low, school.sub.title(), school.color, y + 5, hero, info );
				y = row( high, null, 0, y + 3, hero, info );
			}
		} else {
			RenderedTextBlock none = PixelScene.renderTextBlock( Messages.get( this, "no_school" ), 6 );
			none.maxWidth( WIDTH );
			none.hardlight( 0x8898B0 );
			none.setPos( 0, y + 4 );
			add( none );
			y = none.bottom();
		}
		resize( WIDTH, (int) Math.ceil( y ) );

		if (SPDSettings.interfaceSize() != 2) offset( 0, (int) (GameScene.uiCamera.height / 2 - 30 - height / 2) );
	}

	private static ItemSprite book( ArcaneTome tome ){
		return tome == null ? new ItemSprite( com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet.ARCANE_TOME ) : new ItemSprite( tome );
	}

	private float tabs( final ArcaneTome tome, final Hero hero, final boolean info, float y ){
		School[] all = School.elements();
		int cols = wide ? 11 : 6;
		float gap = wide ? 1 : 2, w = (int) ((WIDTH - gap * (cols - 1)) / cols), left = (int) ((WIDTH - w * cols - gap * (cols - 1)) / 2);
		int last = all.length % cols;
		for (int i = 0; i < all.length; i++){
			//덜 찬 마지막 줄은 가운데로
			float x = left + i % cols * (w + gap) + (last > 0 && i / cols == all.length / cols ? (cols - last) * (w + gap) / 2f : 0), top = y + i / cols * (18 + gap);
			final School s = all[i];
			Tab t = new Tab( s, hero ){
				@Override
				protected void onClick(){
					if (mana.tab() == s) return;
					mana.setTab( s );
					GameScene.show( new WndMageSpells( tome, hero, info ) );
					hide();
				}
			};
			t.setRect( x, top, w, 18 );
			add( t );
		}
		return y + (all.length + cols - 1) / cols * (18 + gap);
	}

	//학파 하나를 고르는 칸: 지금 보는 학파는 그 빛깔로 밝고, 구슬이 모인 학파에는 작은 구슬이 켜짐
	private class Tab extends Button {
		private final ColorBlock edge, body, orb;
		private final HeroIcon icon;
		private final School school;

		Tab( School s, Hero hero ){
			school = s;
			boolean now = mana.tab() == s;
			MageGrand.Orbs o = hero.buff( MageGrand.Orbs.class );
			edge = new ColorBlock( 1, 1, now ? 0xFF000000 | s.color : 0xFF24386C );
			body = new ColorBlock( 1, 1, now ? 0xFF203868 : 0xFF0C1430 );
			icon = new HeroIcon( s.sub );
			if (!now) icon.alpha( 0.6f );
			orb = new ColorBlock( 3, 3, 0xFF000000 | s.color );
			orb.visible = o != null && o.has( s );
			add( edge ); add( body ); add( icon ); add( orb );
		}

		@Override
		protected void layout(){
			super.layout();
			if (orb == null) return;
			edge.size( width, height );         edge.x = x;     edge.y = y;
			body.size( width - 2, height - 2 ); body.x = x + 1; body.y = y + 1;
			icon.x = x + (width - icon.width()) / 2f;
			icon.y = y + (height - icon.height()) / 2f;
			PixelScene.align( icon );
			orb.x = x + width - 4;
			orb.y = y + 1;
		}

		@Override
		protected String hoverText(){ return Messages.titleCase( school.sub.title() ); }
	}

	private float row( ArrayList<MageSpell> spells, String name, int color, float y, Hero hero, boolean info ){
		float top = y + 1;
		if (name != null){
			RenderedTextBlock head = PixelScene.renderTextBlock( name, 6 );
			head.hardlight( color );
			head.setPos( (WIDTH - head.width()) / 2f, y );
			PixelScene.align( head );
			add( head );
			float side = (WIDTH - head.width()) / 2f - 4, ly = y + head.height() / 2f;
			if (side > 2){
				block( 0, ly, side, 1, 0xFF34507C );
				block( WIDTH - side, ly, side, 1, 0xFF34507C );
			}
			top = head.bottom() + 3;
		}
		float space = Math.min( 6, (WIDTH - spells.size() * BTN) / (float) Math.max( 1, spells.size() - 1 ) ), x = (WIDTH - spells.size() * (BTN + space) + space) / 2f;
		for (MageSpell s : spells){
			SpellButton b = new SpellButton( s, hero, info );
			b.setRect( x, top, BTN, BTN );
			add( b );
			x += BTN + space;
		}
		return top + BTN + 9;
	}

	private void block( float x, float y, float w, float h, int color ){
		ColorBlock b = new ColorBlock( w, h, color );
		b.x = x;
		b.y = y;
		add( b );
	}

	private class SpellButton extends IconButton {

		private final MageSpell spell;
		private final Hero hero;
		private final boolean info;
		private ColorBlock frame, inner, shine;
		private BitmapText cost;

		SpellButton( MageSpell spell, Hero hero, boolean info ){
			super( spell.icon( true ) );
			this.spell = spell;
			this.hero = hero;
			this.info = info;
			boolean quick = mana.quick() == spell, known = spell.learned( hero );
			frame = new ColorBlock( 1, 1, quick ? 0xFFE0B040 : 0xFF34507C );
			inner = new ColorBlock( 1, 1, 0xFF0C1430 );
			shine = new ColorBlock( 1, 1, quick ? 0xFF8A6A30 : 0xFF24386C );
			addToBack( shine );
			addToBack( inner );
			addToBack( frame );
			cost = new BitmapText( PixelScene.pixelFont );
			if (!known) cost.text( spell.advanced() ? "boss" : "lv" + spell.learnLevel() );
			else if (spell == MageSpell.BLINK && mana.blinkCd > 0) cost.text( mana.blinkCd + "t" );
			else cost.text( Integer.toString( spell.cost( hero ) ) );
			cost.measure();
			cost.hardlight( !known ? 0x8890A0 : quick ? 0xFFFF44 : 0x9CD8FF );
			add( cost );
			dim();
		}

		private void dim(){
			icon.alpha( MageCast.canUse( hero, spell ) || (info && spell.learned( hero )) ? 1f : 0.35f );
		}

		@Override
		protected void onPointerUp(){
			super.onPointerUp();
			dim();
		}

		@Override
		protected void layout(){
			super.layout();
			if (frame == null) return;
			frame.size( width + 2, height + 2 ); frame.x = x - 1; frame.y = y - 1;
			inner.size( width, height );         inner.x = x;     inner.y = y;
			shine.size( width, 1 );              shine.x = x;     shine.y = y;
			cost.x = x + (width - cost.width()) / 2f;
			cost.y = y + height + 1;
			PixelScene.align( cost );
		}

		private void showInfo(){
			String d = spell.desc( hero, MageCast.lvl( hero ) ) + "\n\n" + Messages.get( WndMageSpells.class, "cost", spell.cost( hero ) );
			if (!spell.learned( hero )) d += "\n\n" + (spell.advanced() ? Messages.get( WndMageSpells.class, "learn_boss", spell.needBosses(), Mana.bosses( hero ) ) : Messages.get( WndMageSpells.class, "learn_at", spell.learnLevel() ));
			GameScene.show( new WndTitledMessage( spell.icon( true ), Messages.titleCase( spell.title() ), d ) );
		}

		@Override
		protected void onClick(){
			if (info || !spell.learned( hero )) showInfo();
			else {
				hide();
				MageCast.use( hero, spell );
			}
		}

		@Override
		protected boolean onLongClick(){
			if (!spell.learned( hero )) return false;
			hide();
			mana.setQuick( spell );
			return true;
		}

		@Override
		protected void onRightClick(){
			if (spell.learned( hero )){
				hide();
				mana.setQuick( spell );
			}
		}

		@Override
		protected String hoverText(){
			return "_" + Messages.titleCase( spell.title() ) + "_";
		}
	}
}
